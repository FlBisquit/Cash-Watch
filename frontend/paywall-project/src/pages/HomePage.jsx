import { useState } from "react";
import { createPost, getPosts, updatePost } from "../api.js";
import { useAuth } from "../store/useAuth.js";
import AuthForm from "../components/AuthForm.jsx";
import ProfileCard from "../components/ProfileCard.jsx";
import PostForm from "../components/PostForm.jsx";
import PostsFeed from "../components/PostsFeed.jsx";

const emptyPost = {
  title: "",
  content: "",
  image: "",
  is_paid: false,
  price: "",
};

function postPayload(form) {
  const isPaid = Boolean(form.is_paid);
  const price = form.price === "" ? 0 : Number(form.price);
  return {
    title: form.title.trim(),
    content: form.content.trim(),
    image: form.image.trim() || null,
    is_paid: isPaid,
    price: isPaid ? price : 0,
  };
}

export default function HomePage() {
  const { token, profile, isLogin, error, loading, handleAuthSubmit, toggleMode, logout } = useAuth();
  const [posts, setPosts] = useState([]);
  const [postsLoading, setPostsLoading] = useState(false);
  const [postError, setPostError] = useState("");
  const [savingPost, setSavingPost] = useState(false);
  const [newPost, setNewPost] = useState(emptyPost);
  const [editingId, setEditingId] = useState(null);
  const [editPost, setEditPost] = useState(emptyPost);
  const [loadedForToken, setLoadedForToken] = useState(null);

  async function loadPosts(currentToken = token) {
    if (!currentToken) {
      setPosts([]);
      setPostError("");
      setPostsLoading(false);
      return;
    }
    setPostsLoading(true);
    try {
      const data = await getPosts(currentToken);
      setPosts(data);
      setPostError("");
    } catch (err) {
      if (err.status === 401) {
        logout();
      } else {
        setPostError(err.message);
      }
    } finally {
      setPostsLoading(false);
    }
  }

  if (loadedForToken !== token) {
    setLoadedForToken(token);
    void loadPosts(token);
  }

  async function handleCreatePost(e) {
    e.preventDefault();
    if (!token) {
      setPostError("Войдите, чтобы создать пост.");
      return;
    }
    setSavingPost(true);
    setPostError("");
    try {
      await createPost(postPayload(newPost), token);
      setNewPost(emptyPost);
      await loadPosts(token);
    } catch (err) {
      if (err.status === 401) {
        logout();
      } else {
        setPostError(err.message);
      }
    } finally {
      setSavingPost(false);
    }
  }

  function startEdit(post) {
    setEditingId(post.id);
    setPostError("");
    setEditPost({
      title: post.title,
      content: post.content,
      image: post.image || "",
      is_paid: Boolean(post.is_paid),
      price: post.is_paid ? String(post.price ?? "") : "",
    });
  }

  function cancelEdit() {
    setEditingId(null);
    setEditPost(emptyPost);
  }

  async function handleUpdatePost(e) {
    e.preventDefault();
    if (!token || !editingId) return;
    setSavingPost(true);
    setPostError("");
    try {
      await updatePost(editingId, postPayload(editPost), token);
      cancelEdit();
      await loadPosts(token);
    } catch (err) {
      if (err.status === 401) {
        logout();
      } else {
        setPostError(err.message);
      }
    } finally {
      setSavingPost(false);
    }
  }

  return (
    <>
      {!token ? (
        <AuthForm
          isLogin={isLogin}
          loading={loading}
          error={error}
          onSubmit={handleAuthSubmit}
          onToggleMode={toggleMode}
        />
      ) : (
        <>
          <ProfileCard profile={profile} error={error} />

          <section className="card">
            <h2>Новый пост</h2>
            <PostForm
              form={newPost}
              setForm={setNewPost}
              onSubmit={handleCreatePost}
              submitLabel="Опубликовать"
              saving={savingPost}
            />
          </section>

          <PostsFeed
            posts={posts}
            loading={postsLoading}
            error={postError}
            onRefresh={() => loadPosts(token)}
            editingId={editingId}
            editForm={editPost}
            setEditForm={setEditPost}
            saving={savingPost}
            onStartEdit={startEdit}
            onCancelEdit={cancelEdit}
            onUpdate={handleUpdatePost}
          />
        </>
      )}
    </>
  );
}
