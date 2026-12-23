import { useCallback, useEffect, useState } from "react";
import {
  addComment,
  buyPost,
  deleteComment,
  deletePost,
  getComments,
  getPosts,
  likePost,
  updatePost,
  viewPost,
} from "../api.js";
import { useAuth } from "../store/useAuth.js";
import AuthForm from "../components/AuthForm.jsx";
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

export default function HomePage({ onOpenProfile, postsVersion = 0 }) {
  const { token, isLogin, error, loading, handleAuthSubmit, toggleMode, logout } = useAuth();
  const [posts, setPosts] = useState([]);
  const [postsLoading, setPostsLoading] = useState(false);
  const [postError, setPostError] = useState("");
  const [savingPost, setSavingPost] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [editPost, setEditPost] = useState(emptyPost);

  const loadPosts = useCallback(
    async (currentToken = token, { silent = false } = {}) => {
      if (!currentToken) {
        setPosts([]);
        setPostError("");
        setPostsLoading(false);
        return;
      }
      if (!silent) setPostsLoading(true);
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
        if (!silent) setPostsLoading(false);
      }
    },
    [token, logout],
  );

  useEffect(() => {
    let cancelled = false;
    void Promise.resolve().then(() => {
      if (!cancelled) void loadPosts(token);
    });
    return () => {
      cancelled = true;
    };
  }, [token, postsVersion, loadPosts]);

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

  async function handleView(postId) {
    try {
      const result = await viewPost(postId, token);
      setPosts((previous) =>
        previous.map((post) =>
          post.id === postId ? { ...post, views: result.views ?? (post.views || 0) + 1 } : post,
        ),
      );
    } catch (err) {
      if (err.status === 401) {
        logout();
      } else {
        setPostError(err.message);
      }
    }
  }

  async function handleDeletePost(postId) {
    try {
      await deletePost(postId, token);
      if (editingId === postId) cancelEdit();
      setPosts((previous) => previous.filter((post) => post.id !== postId));
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
    }
  }

  async function handleLike(postId) {
    try {
      const state = await likePost(postId, token);
      setPosts((previous) =>
        previous.map((post) => (post.id === postId ? { ...post, ...state } : post)),
      );
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
    }
  }

  async function handleBuy(postId) {
    try {
      const bought = await buyPost(postId, token);
      setPosts((previous) => previous.map((post) => (post.id === postId ? bought : post)));
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
    }
  }

  async function handleLoadComments(postId) {
    try {
      return await getComments(postId, token);
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
    }
  }

  async function handleAddComment(postId, content, parentId = null) {
    try {
      const comment = await addComment(postId, content, token, parentId);
      setPosts((previous) =>
        previous.map((post) =>
          post.id === postId
            ? { ...post, comments_count: (post.comments_count || 0) + 1 }
            : post,
        ),
      );
      return comment;
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
    }
  }

  async function handleDeleteComment(commentId, postId) {
    try {
      await deleteComment(commentId, token);
      setPosts((previous) =>
        previous.map((post) =>
          post.id === postId
            ? {
                ...post,
                comments_count: Math.max(0, (post.comments_count || 0) - 1),
              }
            : post,
        ),
      );
    } catch (err) {
      if (err.status === 401) logout();
      throw err;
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
          <PostsFeed
            posts={posts}
            loading={postsLoading}
            error={postError}
            onRefresh={() => loadPosts(token, { silent: true })}
            editingId={editingId}
            editForm={editPost}
            setEditForm={setEditPost}
            saving={savingPost}
            token={token}
            onStartEdit={startEdit}
            onCancelEdit={cancelEdit}
            onUpdate={handleUpdatePost}
            onDelete={handleDeletePost}
            onLike={handleLike}
            onBuy={handleBuy}
            onLoadComments={handleLoadComments}
            onAddComment={handleAddComment}
            onDeleteComment={handleDeleteComment}
            onOpenProfile={onOpenProfile}
            onView={handleView}
          />
        </>
      )}
    </>
  );
}
